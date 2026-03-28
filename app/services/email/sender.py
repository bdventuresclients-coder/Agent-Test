"""Unified email sender — routes to Gmail API or SMTP based on account provider."""
from sqlalchemy.orm import Session
from app.models.email_account import EmailAccount, EmailProvider
from app.services.email import gmail_sender, smtp_sender


def send_email(
    db: Session,
    account: EmailAccount,
    to_address: str,
    subject: str,
    body_html: str,
    from_name: str | None = None,
    reply_to: str | None = None,
    message_id: str | None = None,
) -> None:
    """Send one email from the given account and increment its sent_today counter."""
    _from_name = from_name or account.label or account.email_address

    if account.provider == EmailProvider.gmail:
        if not account.gmail_credentials:
            raise ValueError(f"Gmail account {account.email_address} has no credentials stored.")
        updated_creds = gmail_sender.send_gmail(
            creds_dict=account.gmail_credentials,
            from_address=account.email_address,
            from_name=_from_name,
            to_address=to_address,
            subject=subject,
            body_html=body_html,
            reply_to=reply_to,
            message_id=message_id,
        )
        # Persist refreshed token
        account.gmail_credentials = updated_creds

    elif account.provider == EmailProvider.smtp:
        smtp_sender.send_smtp(
            smtp_host=account.smtp_host,
            smtp_port=account.smtp_port or 587,
            username=account.smtp_username,
            password_enc=account.smtp_password_enc,
            from_address=account.email_address,
            from_name=_from_name,
            to_address=to_address,
            subject=subject,
            body_html=body_html,
            reply_to=reply_to,
            message_id=message_id,
        )

    account.sent_today += 1
    db.commit()
