"""Round-robin inbox selection respecting per-account daily limits."""
from sqlalchemy.orm import Session
from app.models.email_account import EmailAccount


def get_available_account(db: Session) -> EmailAccount | None:
    """Return the next active account that hasn't hit its daily limit."""
    accounts = (
        db.query(EmailAccount)
        .filter(EmailAccount.active == True)
        .order_by(EmailAccount.sent_today.asc())
        .all()
    )
    for account in accounts:
        if account.sent_today < account.daily_limit:
            return account
    return None


def total_capacity_remaining(db: Session) -> int:
    """Total emails that can still be sent today across all accounts."""
    accounts = db.query(EmailAccount).filter(EmailAccount.active == True).all()
    return sum(max(0, a.daily_limit - a.sent_today) for a in accounts)
