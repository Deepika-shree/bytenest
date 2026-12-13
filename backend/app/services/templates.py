from html import escape

from ..models import ContactEnquiry


def _wrap(title: str, rows: list[tuple[str, str]], link: str | None, note: str = "") -> tuple[str, str]:
    text = title + "\n\n" + "\n".join(f"{k}: {v}" for k, v in rows)
    if link:
        text += f"\n\nOpen in admin dashboard: {link}"
    if note:
        text += f"\n\n{note}"
    trs = "".join(f'<tr><td style="padding:6px 12px 6px 0;color:#5A6772;vertical-align:top">{escape(k)}</td>'
                  f'<td style="padding:6px 0;white-space:pre-wrap">{escape(v)}</td></tr>' for k, v in rows)
    btn = (f'<p><a href="{escape(link, quote=True)}" style="display:inline-block;background:#2463A6;color:#fff;'
           f'padding:10px 18px;text-decoration:none;border-radius:4px">Open in admin dashboard</a></p>') if link else ""
    html = (f'<div style="font-family:Arial,sans-serif;color:#202A32;max-width:640px"><h2 style="color:#142B3A">{escape(title)}</h2>'
            f'<table>{trs}</table>{btn}<p style="color:#5A6772;font-size:13px">{escape(note)}</p></div>')
    return text, html


def enquiry_notification(e: ContactEnquiry, link: str):
    rows = [("Reference", e.reference), ("Name", e.name), ("Email", e.email), ("Organisation", e.organisation or "-"),
            ("Service", e.service), ("Budget", e.budget), ("Subject", e.subject), ("Message", e.description)]
    t, h = _wrap("New project enquiry", rows, link, "Reply from the dashboard, or reply to this email: Reply-To is the customer.")
    return f"New enquiry {e.reference}: {e.subject}", t, h


def visitor_ack(e: ContactEnquiry):
    rows = [("Reference", e.reference), ("Subject", e.subject)]
    t, h = _wrap("We received your enquiry", rows, None, "Thanks for contacting ByteNest. We will reply to this email address. If you did not submit this, you can ignore this message.")
    return f"We received your enquiry ({e.reference})", t, h


def waitlist_notification(email: str, link: str):
    t, h = _wrap("New BizFlow early-access registration", [("Email", email)], link)
    return "New BizFlow early-access registration", t, h


def community_notification(email: str, link: str):
    t, h = _wrap("New community registration", [("Email", email), ("Consent to updates", "Yes (recorded)")], link)
    return "New ByteNest community registration", t, h


def reply_email(body: str):
    text = body + "\n\n--\nByteNest Technologies"
    html = (f'<div style="font-family:Arial,sans-serif;color:#202A32;max-width:640px;white-space:pre-wrap">{escape(body)}</div>'
            f'<p style="font-family:Arial,sans-serif;color:#5A6772;font-size:13px">ByteNest Technologies</p>')
    return text, html
