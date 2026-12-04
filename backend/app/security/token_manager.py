from cryptography.fernet import Fernet, InvalidToken
from app.config import settings

def _fernet():
    if not settings.token_encryption_key:
        raise RuntimeError("TOKEN_ENCRYPTION_KEY is not configured")
    return Fernet(settings.token_encryption_key.encode())

def encrypt_secret(value):
    return _fernet().encrypt(value.encode()).decode()

def decrypt_secret(value):
    try:
        return _fernet().decrypt(value.encode()).decode()
    except InvalidToken as exc:
        raise RuntimeError("Cannot decrypt stored credential; check TOKEN_ENCRYPTION_KEY") from exc
