"""Read new inbound replies via IMAP."""
import imaplib
import email
from email.header import decode_header
from typing import Generator
from app.models.email_account import EmailAccount, EmailProvider
from app.services.email.crypto import decrypt_password


def _decode_header_value(value: str | None) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(str(part))
    return " ".join(decoded)


def _get_body(msg: email.message.Message) -> str:
    """Extract plain text or HTML body from email message."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            if ct == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    body = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
                    break
            elif ct == "text/html" and not body:
                payload = part.get_payload(decode=True)
                if payload:
                    body = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            body = payload.decode(msg.get_content_charset() or "utf-8", errors="replace")
    return body


def fetch_unseen_replies(account: EmailAccount) -> Generator[dict, None, None]:
    """
    Connect to the account's IMAP server and yield unseen messages as dicts:
    {message_id, from_email, subject, body, in_reply_to}
    """
    if account.provider == EmailProvider.gmail:
        host = "imap.gmail.com"
        port = 993
        # For Gmail, use the access token if available, else fall back to app password via SMTP creds
        # Gmail IMAP with OAuth2 requires XOAUTH2 — for simplicity we support app passwords here.
        # Full OAuth2 IMAP support can be added via imaplib + XOAUTH2 string.
        if not account.smtp_username or not account.smtp_password_enc:
            return  # No IMAP credentials configured
        username = account.smtp_username
        password = decrypt_password(account.smtp_password_enc)
    else:
        host = account.imap_host or account.smtp_host
        port = account.imap_port or 993
        if not host or not account.smtp_username or not account.smtp_password_enc:
            return
        username = account.smtp_username
        password = decrypt_password(account.smtp_password_enc)

    try:
        mail = imaplib.IMAP4_SSL(host, port)
        mail.login(username, password)
        mail.select("INBOX")

        _, data = mail.search(None, "UNSEEN")
        uids = data[0].split()

        for uid in uids:
            _, msg_data = mail.fetch(uid, "(RFC822)")
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw)

            yield {
                "message_id": msg.get("Message-ID", "").strip(),
                "in_reply_to": msg.get("In-Reply-To", "").strip(),
                "from_email": _decode_header_value(msg.get("From")),
                "subject": _decode_header_value(msg.get("Subject")),
                "body": _get_body(msg),
            }

        mail.logout()
    except Exception as exc:
        # Log but don't crash the poller
        print(f"IMAP error for {account.email_address}: {exc}")
