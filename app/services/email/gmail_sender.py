"""Send email via Gmail API using stored OAuth2 credentials."""
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build


def _build_service(creds_dict: dict):
    creds = Credentials(
        token=creds_dict.get("token"),
        refresh_token=creds_dict.get("refresh_token"),
        token_uri=creds_dict.get("token_uri", "https://oauth2.googleapis.com/token"),
        client_id=creds_dict.get("client_id"),
        client_secret=creds_dict.get("client_secret"),
        scopes=creds_dict.get("scopes"),
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("gmail", "v1", credentials=creds), creds


def send_gmail(
    creds_dict: dict,
    from_address: str,
    from_name: str | None,
    to_address: str,
    subject: str,
    body_html: str,
    reply_to: str | None = None,
    message_id: str | None = None,
) -> dict:
    """Send an email via Gmail API. Returns updated credentials dict."""
    service, updated_creds = _build_service(creds_dict)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    from_field = f"{from_name} <{from_address}>" if from_name else from_address
    msg["From"] = from_field
    msg["To"] = to_address
    if reply_to:
        msg["Reply-To"] = reply_to
    if message_id:
        msg["Message-ID"] = message_id

    msg.attach(MIMEText(body_html, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()

    # Return possibly-refreshed credentials so caller can persist them
    return {
        "token": updated_creds.token,
        "refresh_token": updated_creds.refresh_token,
        "token_uri": updated_creds.token_uri,
        "client_id": updated_creds.client_id,
        "client_secret": updated_creds.client_secret,
        "scopes": updated_creds.scopes,
    }
