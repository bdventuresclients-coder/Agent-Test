import json
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google_auth_oauthlib.flow import Flow
from app.database import get_db
from app.models.email_account import EmailAccount, EmailProvider
from app.schemas.email_account import SMTPAccountCreate, EmailAccountOut, UpdateDailyLimit
from app.services.email.crypto import encrypt_password
from app.config import get_settings

router = APIRouter(prefix="/email-accounts", tags=["Email Accounts"])

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://mail.google.com/",  # includes IMAP
]


@router.get("", response_model=list[EmailAccountOut])
def list_accounts(db: Session = Depends(get_db)):
    return db.query(EmailAccount).order_by(EmailAccount.created_at).all()


@router.post("/smtp", response_model=EmailAccountOut, status_code=201)
def connect_smtp(payload: SMTPAccountCreate, db: Session = Depends(get_db)):
    existing = db.query(EmailAccount).filter(
        EmailAccount.email_address == str(payload.email_address)
    ).first()
    if existing:
        raise HTTPException(400, "This email address is already connected.")

    account = EmailAccount(
        label=payload.label,
        email_address=str(payload.email_address),
        provider=EmailProvider.smtp,
        smtp_host=payload.smtp_host,
        smtp_port=payload.smtp_port,
        smtp_username=payload.smtp_username,
        smtp_password_enc=encrypt_password(payload.smtp_password),
        imap_host=payload.imap_host or payload.smtp_host,
        imap_port=payload.imap_port,
        daily_limit=min(payload.daily_limit, 40),
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@router.get("/gmail/connect")
def gmail_connect():
    """Start Gmail OAuth2 flow — redirect user to Google."""
    settings = get_settings()
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(400, "Google OAuth credentials not configured in .env")

    client_config = {
        "web": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uris": [settings.google_redirect_uri],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }
    flow = Flow.from_client_config(client_config, scopes=GMAIL_SCOPES)
    flow.redirect_uri = settings.google_redirect_uri
    auth_url, _ = flow.authorization_url(access_type="offline", prompt="consent")
    return RedirectResponse(auth_url)


@router.get("/gmail/callback")
def gmail_callback(code: str, db: Session = Depends(get_db)):
    """Handle Gmail OAuth2 callback and store credentials."""
    settings = get_settings()
    client_config = {
        "web": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uris": [settings.google_redirect_uri],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }
    flow = Flow.from_client_config(client_config, scopes=GMAIL_SCOPES)
    flow.redirect_uri = settings.google_redirect_uri
    flow.fetch_token(code=code)
    creds = flow.credentials

    # Get email address from userinfo
    import httpx
    resp = httpx.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {creds.token}"},
    )
    email_address = resp.json().get("email", "unknown@gmail.com")

    existing = db.query(EmailAccount).filter(
        EmailAccount.email_address == email_address
    ).first()
    if existing:
        existing.gmail_credentials = {
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "scopes": list(creds.scopes or []),
        }
        db.commit()
    else:
        account = EmailAccount(
            email_address=email_address,
            provider=EmailProvider.gmail,
            gmail_credentials={
                "token": creds.token,
                "refresh_token": creds.refresh_token,
                "token_uri": creds.token_uri,
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "scopes": list(creds.scopes or []),
            },
            daily_limit=40,
        )
        db.add(account)
        db.commit()

    return RedirectResponse(f"{settings.base_url}/email-accounts?connected={email_address}")


@router.put("/{account_id}/limit", response_model=EmailAccountOut)
def update_limit(account_id: str, payload: UpdateDailyLimit, db: Session = Depends(get_db)):
    account = db.get(EmailAccount, account_id)
    if not account:
        raise HTTPException(404, "Account not found.")
    account.daily_limit = min(payload.daily_limit, 40)
    db.commit()
    db.refresh(account)
    return account


@router.delete("/{account_id}", status_code=204)
def delete_account(account_id: str, db: Session = Depends(get_db)):
    account = db.get(EmailAccount, account_id)
    if not account:
        raise HTTPException(404, "Account not found.")
    db.delete(account)
    db.commit()
