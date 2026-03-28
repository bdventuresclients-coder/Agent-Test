"""Basic email verification: domain MX check + disposable domain list."""
import re
import dns.resolver

DISPOSABLE_DOMAINS = {
    "mailinator.com", "guerrillamail.com", "10minutemail.com", "throwaway.email",
    "yopmail.com", "trashmail.com", "fakeinbox.com", "tempmail.com", "sharklasers.com",
    "maildrop.cc", "dispostable.com", "spamgourmet.com", "mailnull.com", "spamhereplease.com",
}

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


def verify_email_format(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


def verify_email_domain(email: str) -> bool:
    """Check that the domain has MX records and isn't a disposable provider."""
    if not verify_email_format(email):
        return False
    domain = email.split("@")[1].lower()
    if domain in DISPOSABLE_DOMAINS:
        return False
    try:
        records = dns.resolver.resolve(domain, "MX")
        return len(records) > 0
    except Exception:
        return False


def verify_email(email: str) -> bool:
    """Returns True if email passes format + domain checks."""
    return verify_email_domain(email)
