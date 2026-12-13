# ByteNest Technologies: website, API and admin dashboard

```
bytenest/
├── frontend/   React + TypeScript + Vite (public site and /admin dashboard)
├── backend/    FastAPI + SQLAlchemy + Alembic + PostgreSQL
├── docker-compose.yml   local PostgreSQL only
└── README.md
```

BizFlow's real SaaS backend is a **separate project**. Here, BizFlow only has an early-access email list.

## What is implemented

- `POST /api/v1/contact`, `POST /api/v1/waitlist/bizflow`, `POST /api/v1/community/join`: validated, stored in PostgreSQL, rate-limited, honeypot-protected, duplicate-protected. Notifications go to `NOTIFY_EMAIL` (default `bytenesttechnologies06@gmail.com`) with a link to the record in the dashboard.
- Admin dashboard at `/admin`: sign-in (Argon2id password hashes, HttpOnly session cookie, CSRF token), enquiry list with search, status filter, pagination and CSV export, enquiry detail with full conversation, status updates, in-dashboard **Reply**, BizFlow waitlist, community registrations, sign-out.
- Replies: From = `MAIL_FROM_EMAIL` (the ByteNest address), To = the customer's stored address, Subject = `Re: <original subject>`. Each attempt is stored in `email_messages` and `email_logs` with an honest status. Duplicate clicks are blocked by an idempotency key.
- Notification emails set **Reply-To = the customer**, so you can also answer straight from Gmail. (Replies made in Gmail are not captured in the dashboard history; there is no inbound mail sync.)
- Contact enquiries can also be answered by the optional acknowledgement email to the visitor (`SEND_VISITOR_ACK`). Community members are never emailed by the system; only ByteNest is notified.

### Email status semantics

| Status | Meaning |
|---|---|
| `accepted` | The SMTP server accepted the message. **Not** proof of inbox delivery. |
| `failed` | The server rejected it or could not be reached. Error text is shown in the dashboard. |
| `delivered`, `bounced` | Exist in the schema but are **not set by this delivery**: they need provider webhooks (e.g. a transactional provider). Gmail SMTP offers none. |

## Prerequisites

Python 3.11+, Node.js 20+, Docker (for local PostgreSQL) or any PostgreSQL 14+.

## Run locally (exact commands)

```bash
# 1. PostgreSQL
docker compose up -d db

# 2. Backend
cd backend
python -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
cp .env.example .env                 # Windows: copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"   # paste into SECRET_KEY in .env
alembic upgrade head
python -m app.cli create-admin --email you@example.com          # prompts for a 12+ character password
uvicorn app.main:app --reload --port 8000

# 3. Frontend (new terminal)
cd frontend
npm install
cp .env.example .env
npm run dev                          # http://localhost:5173  (admin: /admin)
```

API docs (development only): http://localhost:8000/api/docs. They are disabled when `ENVIRONMENT=production`.

For local development with no email credentials, set `EMAIL_PROVIDER=console`: nothing is sent, and the dashboard will show replies as **failed**. That is intentional, so you never mistake a dev run for a real send.

## Tests and build

```bash
cd backend && pytest                 # uses in-memory SQLite and a fake email provider: no real email, no real data
cd frontend && npm run build         # type-checks and builds
```

Tests run on SQLite for speed and isolation; run `alembic upgrade head` against a scratch PostgreSQL database once to confirm the migration on the real engine.

## Email setup (manual steps for you)

The brief requires the sender to be `bytenesttechnologies06@gmail.com`.

**Option A (implemented and default): Gmail SMTP with an App Password**
1. Sign in to that Google account and turn on 2-Step Verification (App Passwords are only available when it is on).
2. Open https://myaccount.google.com/apppasswords, create an app password named "ByteNest website", copy the 16 characters.
3. Put it in the backend host's environment as `SMTP_PASSWORD`. Keep `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`, `SMTP_USERNAME` and `MAIL_FROM_EMAIL` as that Gmail address.
4. Treat the app password like the account password: anyone holding it can send as ByteNest without a second factor. Revoke it at the same page if it leaks.

Trade-offs: no delivery or bounce webhooks, and Google may throttle or block bulk or suspicious sending. That is fine for a low-volume enquiry inbox, but not for marketing mail.

**Option B (later, if you want delivery tracking): a transactional provider on your own domain.** Brevo's free plan allows 300 emails/day, but it will not send *as* a `@gmail.com` address; it substitutes its own sender and asks for a domain you own. With your own domain you would set `MAIL_FROM_EMAIL=hello@yourdomain`, configure SPF/DKIM in DNS, and point the SMTP variables at the provider's SMTP relay (copy host/port/credentials from its dashboard). `NOTIFY_EMAIL` can remain the Gmail inbox. Delivered/bounced tracking would additionally need a webhook endpoint, which is not built yet.

### Acceptance check (do this once, with real credentials)
1. Submit the contact form on the site. Confirm the notification arrives at the Gmail inbox with a working dashboard link.
2. Open it, click **Reply**, send. The dashboard should show "Accepted by email server".
3. Confirm the message arrives at the address you submitted, from the ByteNest Gmail address. I could not run this end to end in my environment, so this check is yours.

## Deployment

**Database (PostgreSQL).** Neon currently lists a $0 plan with 1 GB storage per project and 100 compute-hours/month, and compute scales to zero after 5 minutes idle (neon.com/pricing, checked 8 Dec 2026). Any managed PostgreSQL works. Use the connection string as `DATABASE_URL` in the form `postgresql+psycopg2://USER:PASSWORD@HOST/DB?sslmode=require`. Check backups/retention for the plan you choose.

**Backend.** Any host that runs a persistent Python process works (Render, Railway, Fly.io, a small VPS). Pricing and free tiers change; check the provider's current page before relying on one, and note that hosts which sleep idle services will make the first form submission slow.
- Build: `pip install -r requirements.txt`
- Release step: `alembic upgrade head`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips="*"` (a `Procfile` is included)
- Run **one** instance/worker unless you replace the in-memory rate limiter with Redis.

Production environment variables: `ENVIRONMENT=production`, `DATABASE_URL`, `SECRET_KEY` (32+ chars), `COOKIE_SECURE=true`, `CORS_ORIGINS=https://yourdomain`, `FRONTEND_URL=https://yourdomain`, `COOKIE_DOMAIN=.yourdomain` (see below), `SMTP_PASSWORD` and the other email variables. The app refuses to start in production without a strong `SECRET_KEY` or with insecure cookies.

Create the first admin once, from a shell on the backend host: `python -m app.cli create-admin --email you@example.com`.

**Frontend.** Build with `npm run build` and host `dist/` on a static host with an SPA rewrite to `index.html` (`vercel.json` is included). Set `VITE_API_BASE_URL=https://api.yourdomain/api/v1` at build time. Vercel's Hobby plan is restricted to personal, non-commercial use under its terms, so a business site needs a paid Vercel plan or another host whose terms you have checked.

**Domain and HTTPS.** Serve the site at `yourdomain` and the API at `api.yourdomain` (same parent domain). The admin session cookie is `SameSite=Lax`, which only works across those two subdomains, not across unrelated domains. Both hosts provide HTTPS certificates when you attach a custom domain; point the DNS records they show you.

## Security notes

Argon2id password hashing; signed session JWT in an HttpOnly cookie; CSRF token bound into the session and required on every state-changing admin request; Origin check; per-IP rate limits on contact, sign-ups, login and replies; restrictive CORS; security headers; generic error responses (details only in server logs); CSV export neutralises spreadsheet formulas; reply HTML is escaped; secrets only via environment variables.

Known limits: the rate limiter and logout are per-process/stateless (a stolen session token stays valid until it expires in 8 hours); IPs are stored only as salted hashes.


---

# Phase 2: frontend integration, content and dashboard

The backend was **not modified** in this phase. The frontend was checked against the actual route definitions in `backend/app/routes/` (public: `POST /contact`, `/waitlist/bizflow`, `/community/join`; admin: `/admin/auth/login|logout|me`, `GET /admin/enquiries` with `q`/`status`/`page`/`page_size`, `GET /admin/enquiries/{id}`, `PATCH .../status`, `POST .../reply`, `GET /admin/enquiries/export.csv`, `GET /admin/waitlist`, `GET /admin/community`).

## Where things live

| Need | File |
|---|---|
| Email, phone, LinkedIn, GitHub, founder name | `frontend/src/config/site.ts` (single source; used by footer, Contact, About, legal pages, structured data in `index.html`) |
| Founder photo | drop a real photo at `frontend/public/images/founder.jpg` (portrait, about 4:5). Until it exists, a neutral "DS" monogram block is shown. No photo is generated. |
| Articles | `frontend/src/data.ts`, `articles` array. New real article: add an entry with `sample: false` plus optional `date` and `read`. Entries without `sample: false` show a "Sample" label on cards and article pages. |
| API client | `frontend/src/lib/api.ts` (base URL from `VITE_API_BASE_URL`, CSRF header, safe error messages, session-expiry event) |
| Forms | `frontend/src/components/forms.tsx` |
| Admin dashboard | `frontend/src/admin/AdminApp.tsx` (lazy-loaded, no public header/footer, `noindex`) |

The phone link is `tel:+918249733350`, which assumes an Indian number. Change `phoneHref` in `site.ts` if that is wrong.

## Dashboard features and what backs them

Overview (live counts from existing list endpoints: total, per status, waitlist, community), enquiry list with search and status filter, enquiry detail with customer details and the full stored conversation, status update, reply, CSV export, waitlist, community (with consent time), profile and sign-out. Expired sessions return to the sign-in page with a message.

**Retry:** the backend has no retry endpoint. "Retry as a new send" on a failed message reopens the reply box with the failed text; sending creates a new message through the same reply endpoint. Double clicks and network retries are protected by the reply idempotency key.

## Capabilities the backend does not have (and the exact change needed)

- **Date filter.** Not supported. To add: in `backend/app/routes/admin.py` give `_filtered` two optional parameters `created_from` and `created_to` (`datetime | None`), apply `.where(ContactEnquiry.created_at >= created_from)` / `<=` , and add the same query parameters to `list_enquiries` and `export_csv`. Then add two date inputs to the enquiry filter form.
- **"Converted" enquiries.** There is no such status; the backend statuses are `new`, `in_progress`, `replied`, `closed`, and the Overview shows exactly those. Adding a status needs an Alembic migration changing the check constraint, plus `Status` in `schemas/admin.py`.
- **Incoming replies.** Only the original website submission is stored as incoming. Replies the customer sends back (or replies you send from Gmail) are not captured; that needs mailbox sync (IMAP or Gmail API) or an inbound-email webhook.
- **Delivered/bounced status.** Needs a provider with webhooks; Gmail SMTP reports only "accepted".

## Verification status (honest)

Not done in my environment, because it had no network access: `npm install`, `npm run build`, `pytest`, running the app, and any browser testing on desktop or mobile. None of those results exist yet, so nothing here claims they pass. Responsive behaviour was designed in CSS (breakpoints at 560, 640, 700, 800, 860, 900, 960 px) but has not been viewed in a browser.

Run these yourself before deploying, using a **separate test database** and a test mailbox you control:

```bash
cd backend && pytest
cd frontend && npm install && npm run build
```

Manual test script (local, with `EMAIL_PROVIDER=smtp` and real credentials only when you are ready to send to **your own** second address): submit the contact form with an address you own, confirm the notification reaches the Gmail inbox, open the dashboard link, reply, confirm the reply arrives from the ByteNest address; join the waitlist and community with your own test addresses; export CSV; sign out and confirm `/admin/enquiries` redirects to sign-in.

## Production checklist (manual)

1. Database: create PostgreSQL, set `DATABASE_URL`, run `alembic upgrade head`.
2. Backend env: `ENVIRONMENT=production`, `SECRET_KEY`, `COOKIE_SECURE=true`, `CORS_ORIGINS=https://yourdomain`, `FRONTEND_URL=https://yourdomain`, `COOKIE_DOMAIN=.yourdomain`, `SMTP_PASSWORD` (Gmail App Password). The app will not start in production with weak settings.
3. Create the first admin on the server: `python -m app.cli create-admin --email ...`.
4. Frontend: set `VITE_API_BASE_URL=https://api.yourdomain/api/v1`, run `npm run build`, deploy `dist/` with an SPA rewrite so `/admin/...` and other routes serve `index.html` (`vercel.json` included).
5. Domain: site at `yourdomain`, API at `api.yourdomain` (same parent domain, so the SameSite=Lax admin cookie works), HTTPS on both. A localhost API URL will not work in production.
6. Legal: have the Privacy and Terms drafts reviewed; both are marked as drafts on the site.
7. Add the founder photo and replace or remove the sample articles when ready.
