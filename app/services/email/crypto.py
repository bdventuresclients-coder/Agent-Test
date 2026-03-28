"""Encrypt/decrypt SMTP passwords stored in the database."""
from cryptography.fernet import Fernet
from app.config import get_settings


def _fernet() -> Fernet:
    key = get_settings().encryption_key
    if not key:
        # Fallback to a deterministic dev key — NOT for production
        key = "dev_key_replace_me_with_fernet_key_="
        # Generate a valid Fernet key if the fallback isn't valid
        try:
            return Fernet(key.encode())
        except Exception:
            key = Fernet.generate_key()
            return Fernet(key)
    return Fernet(key.encode())


def encrypt_password(plain: str) -> str:
    return _fernet().encrypt(plain.encode()).decode()


def decrypt_password(enc: str) -> str:
    return _fernet().decrypt(enc.encode()).decode()
