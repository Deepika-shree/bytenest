"""Email providers. A provider only reports whether the SMTP/API server ACCEPTED the message.
Delivered/bounced statuses require provider webhooks, which are not implemented here."""
import logging
import smtplib
import ssl
import time
from dataclasses import dataclass
from email.message import EmailMessage
from email.utils import make_msgid, formataddr
from typing import Callable, Protocol

log = logging.getLogger("bytenest.mail")


class EmailSendError(Exception):
    def __init__(self, message: str, transient: bool = False):
        super().__init__(message)
        self.transient = transient


@dataclass
class OutgoingEmail:
    to: str
    subject: str
    text: str
    html: str
    from_email: str
    from_name: str
    reply_to: str | None = None


class EmailProvider(Protocol):
    def send(self, msg: OutgoingEmail) -> str: ...


def _single_line(s: str) -> str:
    return " ".join(s.replace("\r", " ").replace("\n", " ").split())


def build_mime(msg: OutgoingEmail) -> EmailMessage:
    m = EmailMessage()
    m["From"] = formataddr((_single_line(msg.from_name), msg.from_email))
    m["To"] = msg.to
    m["Subject"] = _single_line(msg.subject)
    if msg.reply_to:
        m["Reply-To"] = msg.reply_to
    m["Message-ID"] = make_msgid(domain=msg.from_email.split("@")[-1])
    m.set_content(msg.text)
    m.add_alternative(msg.html, subtype="html")
    return m


class SmtpProvider:
    def __init__(self, host: str, port: int, username: str, password: str, timeout: int = 15):
        self.host, self.port, self.username, self.password, self.timeout = host, port, username, password, timeout

    def send(self, msg: OutgoingEmail) -> str:
        if not (self.username and self.password):
            raise EmailSendError("SMTP credentials are not configured")
        mime = build_mime(msg)
        try:
            ctx = ssl.create_default_context()
            if self.port == 465:
                server = smtplib.SMTP_SSL(self.host, self.port, timeout=self.timeout, context=ctx)
            else:
                server = smtplib.SMTP(self.host, self.port, timeout=self.timeout)
            with server:
                if self.port != 465:
                    server.starttls(context=ctx)
                server.login(self.username, self.password)
                server.send_message(mime)  # raises if any recipient is refused
            return mime["Message-ID"]
        except smtplib.SMTPAuthenticationError as e:
            raise EmailSendError(f"SMTP authentication failed ({e.smtp_code})") from None
        except smtplib.SMTPResponseException as e:
            raise EmailSendError(f"SMTP error {e.smtp_code}", transient=400 <= e.smtp_code < 500) from None
        except smtplib.SMTPRecipientsRefused:
            raise EmailSendError("Recipient address was refused") from None
        except (smtplib.SMTPServerDisconnected, TimeoutError, ConnectionError, OSError):
            raise EmailSendError("Could not reach the mail server", transient=True) from None
        except smtplib.SMTPException as e:
            raise EmailSendError(f"SMTP failure ({type(e).__name__})") from None


class ConsoleProvider:
    """Development only: sends nothing, logs metadata (never the body)."""

    def send(self, msg: OutgoingEmail) -> str:
        log.warning("[console mail provider] NOT SENT. to=%s subject=%s", msg.to, _single_line(msg.subject))
        raise EmailSendError("Console provider does not send email")


def send_with_retry(provider: EmailProvider, msg: OutgoingEmail, attempts: int = 3,
                    sleep: Callable[[float], None] = time.sleep) -> tuple[str, int]:
    """Returns (provider_message_id, attempts_used). Retries transient failures only."""
    last: EmailSendError | None = None
    for i in range(1, attempts + 1):
        try:
            return provider.send(msg), i
        except EmailSendError as e:
            last = e
            if not e.transient or i == attempts:
                e.attempts = i  # type: ignore[attr-defined]
                raise
            sleep(min(2 ** i, 8))
    raise last or EmailSendError("send failed")


def build_provider(settings) -> EmailProvider:
    if settings.email_provider == "smtp":
        return SmtpProvider(settings.smtp_host, settings.smtp_port, settings.smtp_username, settings.smtp_password, settings.smtp_timeout)
    return ConsoleProvider()
